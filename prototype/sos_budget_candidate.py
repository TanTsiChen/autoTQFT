"""Bounded sequential SOS attempts for one unchanged model/run configuration.

The existing SOS stage owns construction, exact verification and artifact
retention. This controller launches that stage in a fresh process group,
measures cost, and selects only completely returned, reopened results. It is
not a daemon, a cross-method scheduler, or a partial-state resume mechanism.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import signal
import subprocess
import sys
import time


POLL_SECONDS = 0.2
THREAD_ENVIRONMENT = ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                      "VECLIB_MAXIMUM_THREADS", "BLIS_NUM_THREADS", "NUMEXPR_NUM_THREADS",
                      "RAYON_NUM_THREADS")
WORKER_CODE = "import sys; from sos_budget_candidate import worker_entry; worker_entry(sys.argv[1])"


def _progress(message):
    try:
        print("SOS budget: " + message, file=sys.stderr, flush=True)
    except OSError:
        pass


def validate_budget(given):
    if type(given) is not dict or set(given) - {
            "wall_seconds", "attempt_seconds", "memory_mib", "threads", "max_attempts"}:
        raise ValueError("unknown SOS execution budget field")
    if "wall_seconds" not in given:
        raise ValueError("SOS execution budget requires wall_seconds")
    budget = {"memory_mib": 2048, "threads": 1, "max_attempts": 3, **given}
    budget.setdefault("attempt_seconds", budget["wall_seconds"])
    for key in ("wall_seconds", "attempt_seconds", "memory_mib"):
        value = budget[key]
        if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
            raise ValueError(key + " must be finite and positive")
    for key in ("threads", "max_attempts"):
        if type(budget[key]) is not int or budget[key] < 1:
            raise ValueError(key + " must be a positive integer")
    if budget["max_attempts"] > 999:
        raise ValueError("at most 999 explicitly numbered SOS attempts")
    return budget


def worker_entry(root):
    """Fixed child action; no arbitrary command, callable or resume input."""
    import lattice_numerics_energy_bound_bridge_candidate as BR
    request = json.load(sys.stdin)
    BR.run_sos_stage(root, **request)


def _rss_bytes(process_group):
    # Both macOS and Linux ps report resident sizes in KiB. Shared pages can
    # be counted more than once; this is a conservative group sum, not a
    # memory reservation or an instantaneous kernel allocation limit.
    result = subprocess.run(["ps", "-axo", "pgid=,rss="], check=True,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            text=True, timeout=2)
    total = 0
    for line in result.stdout.splitlines():
        group, rss = map(int, line.split())
        if group == process_group:
            total += rss * 1024
    return total


def _stop_group(process):
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        process.wait(timeout=0.5)
    except subprocess.TimeoutExpired:
        pass
    # Also stop remaining group children if their leader already returned.
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def _watch_process(process, deadline, memory_bytes, observe):
    peak = 0
    reason = "RETURNED"
    try:
        while process.poll() is None:
            if time.monotonic() >= deadline:
                reason = "TIME_LIMIT"
                break
            try:
                peak = max(peak, _rss_bytes(process.pid))
            except (OSError, ValueError, subprocess.SubprocessError):
                reason = "RESOURCE_MONITOR_FAILED"
                break
            if peak > memory_bytes:
                reason = "MEMORY_LIMIT"
                break
            try:
                observe()
            except Exception:
                pass
            try:
                process.wait(timeout=min(POLL_SECONDS, max(0.001, deadline - time.monotonic())))
            except subprocess.TimeoutExpired:
                pass
    finally:
        _stop_group(process)
    try:
        observe()
    except Exception:
        pass
    return {"stop_reason": reason, "returncode": process.returncode,
            "peak_observed_worker_rss_bytes": peak, "rss_sampling_seconds": POLL_SECONDS}


def _run_attempt(root, request, deadline, budget, log_path):
    environment = dict(os.environ)
    environment.update({key: str(budget["threads"]) for key in THREAD_ENVIRONMENT})
    environment["PYTHONPATH"] = str(Path(__file__).resolve().parent)
    environment["PYTHONDONTWRITEBYTECODE"] = "1"
    started = time.monotonic()
    # The log is operational observation, not a success marker. The stage's
    # result.json appears only after its complete exact export and readback.
    with log_path.open("xb") as log, log_path.open("r", errors="replace") as reader:
        process = subprocess.Popen([sys.executable, "-u", "-B", "-c", WORKER_CODE, str(root)],
                                   stdin=subprocess.PIPE, stdout=log, stderr=subprocess.STDOUT,
                                   env=environment, start_new_session=True)
        def observe():
            for line in reader:
                _progress(line.rstrip())
        try:
            process.stdin.write(json.dumps(request, allow_nan=False).encode())
            process.stdin.close()
            outcome = _watch_process(process, deadline, budget["memory_mib"] * 1024**2, observe)
        except BaseException:
            _stop_group(process)
            raise
    outcome["wall_seconds"] = time.monotonic() - started
    return outcome


def _reopen_returned_stage(root, result_path, expected_inputs, source_hash):
    """Reopen this process's completely verified unit under identical inputs.

    This is byte/binding validation of a just-returned qualified stage. It is
    not a replacement for the public exact artifact verifier for outside input.
    """
    import lattice_numerics_energy_bound_bridge_candidate as BR
    result = json.loads(BR.run_file(root, result_path).read_bytes())
    if result["inputs"] != expected_inputs:
        raise ValueError("completed SOS attempt changed scientific inputs")
    if result["run"]["status"] != "COMPLETED":
        return result, None, None
    if any(result["validation"].get(key) is not True for key in
           ("exact_certificate_replayed", "artifact_readback_passed", "same_model_snapshot", "same_energy_scope")):
        raise ValueError("incomplete SOS attempt validation")
    if result["environment"]["python_version"] != platform.python_version():
        raise ValueError("SOS attempt runtime changed")
    for package, version in result["environment"]["packages"].items():
        try:
            current = importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:
            current = None
        if version != current:
            raise ValueError("SOS attempt dependency changed")
    if len(result["artifacts"]) != 1:
        raise ValueError("one completed SOS artifact required")
    item = result["artifacts"][0]
    output = result_path.rsplit("/", 1)[0]
    if item["path"] != output + "/energy_bound.json":
        raise ValueError("attempt artifact path changed")
    raw = BR.run_file(root, item["path"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != item["sha256"]:
        raise ValueError("attempt artifact hash changed")
    artifact = json.loads(raw)
    if artifact["implementation"]["source_sha256"] != source_hash:
        raise ValueError("SOS verifier source changed during execution")
    if (artifact["data"]["hamiltonian_id"] != expected_inputs["hamiltonian_id"] or
            artifact["data"]["energy_scope"] != expected_inputs["energy_scope"] or
            artifact["model_snapshot_sha256"] != expected_inputs["model_snapshot_sha256"]):
        raise ValueError("completed SOS artifact subject changed")
    if sorted(p["role"] for p in artifact["payloads"]) != sorted(BR.PAYLOAD_FILES):
        raise ValueError("incomplete SOS payload accounting")
    for payload in artifact["payloads"]:
        if payload["path"] != output + "/" + BR.PAYLOAD_FILES[payload["role"]]:
            raise ValueError("mixed SOS attempt payloads")
        data = BR.run_file(root, payload["path"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != payload["sha256"]:
            raise ValueError("completed SOS payload hash changed")
    return result, artifact, raw


def _diagnose(result, target, reference_requested=False):
    if result["comparison"]["status"] == "WITHIN_TARGET":
        return {"action": "TARGET_REACHED"}
    good = [entry for entry in result["bounds"] if entry["certified"]]
    if not good:
        return {"action": "INSPECT_UNRESOLVED_ATTEMPT"}
    entry = max(good, key=lambda item: item["lower_bound"])
    objective = entry.get("numerical_objective")
    if objective is None:
        return {"action": "REVIEW_METHOD_SCOPE_OR_SEARCH_WIDTH"}
    loss = max(0.0, objective - entry["lower_bound"])
    residuals = entry.get("native_residuals") or {}
    residual = max((abs(value) for value in residuals.values()
                    if type(value) in (int, float) and math.isfinite(value)), default=0.0)
    action = ("IMPROVE_NUMERICAL_CONVERGENCE" if entry.get("solver_status") == "optimal_inaccurate" or residual > target / 4
              else "REDUCE_CERTIFICATE_REPAIR_LOSS" if loss > target / 4
              else "BOUND_RETAINED_REFERENCE_NEEDED" if not reference_requested
              else "REVIEW_STRONGER_HIERARCHY")
    return {"action": action, "numerical_objective": objective,
            "certificate_repair_loss": loss, "largest_reported_residual": residual,
            "diagnostic_only": True}


def run_sos_budget(root, config_path, *, execution_budget, plan_only=False,
                   levels=("auto",), method_budget=None, solver_options=None,
                   target_total_error="1e-4", operator_algebra="auto", translation_shape=None,
                   hamiltonian_path=None, scope_path=None, reference_path=None):
    """Run one finite SOS plan, retaining the best completed exact artifact."""
    started = time.monotonic()
    import lattice_numerics_energy_bound_bridge_candidate as BR
    import pauli_hamiltonian_candidate as PH
    import sos_dmrg_comparison_candidate as C
    from fractions import Fraction
    budget = validate_budget(execution_budget)
    if os.name != "posix":
        raise ValueError("SOS process-group budgets require POSIX")
    root = Path(root).resolve()
    config, h, scope, inputs = BR.load_run_inputs(root, config_path,
        hamiltonian_path=hamiltonian_path, scope_path=scope_path)
    target_exact = Fraction(BR.literal_decimal(target_total_error))
    if target_exact <= 0:
        raise ValueError("target_total_error must be positive")
    target = float(target_exact)
    selection = (C.select_sos_method(h, scope=scope, operator_algebra=operator_algebra,
                                    translation_shape=translation_shape, **(method_budget or {}))
                 if tuple(levels) == ("auto",) else {"policy": "explicit", "levels": list(levels)})
    controls = dict(solver_options or {})
    automatic = tuple(levels) == ("auto",)
    if automatic:
        planned = []
        if selection["level"] != "termwise" and budget["max_attempts"] > 1:
            planned.append({"level": "termwise", "purpose": "retain_inexpensive_incumbent", "controls": {}})
        primary = {**selection["controls"], **controls}
        planned.append({"level": selection["level"], "purpose": "structural_method", "controls": primary})
    else:
        if not levels or "auto" in levels or len(set(levels)) != len(levels):
            raise ValueError("explicit SOS levels must be nonempty, distinct, and exclude auto")
        planned = [{"level": level, "purpose": "explicit_method", "controls": controls} for level in levels]
    plan = {"selection": selection, "execution_budget": budget, "attempts": planned,
            "parallel_workers": 1, "wall_time_forecast": None,
            "memory_policy": "sampled process-group RSS; stop on observed excess; no reservation",
            "reference_policy": "read after exact retention; target stopping only, never construction input"}
    if plan_only:
        return plan
    # Exercise the actual resource monitor before any science launch.
    _rss_bytes(os.getpgrp())
    run = config["run"]["run_directory"]
    output = BR.sos_output_directory(run)
    output_path = BR.run_file(root, output)
    if any((parent / ".git").exists() for parent in output_path.resolve().parents):
        raise ValueError("SOS runs require an external writable root")
    output_path.mkdir(parents=True, exist_ok=False)
    (output_path / "attempts").mkdir()
    BR.write_run_metadata(root, output + "/plan.json", plan)
    source_hash = BR.source_closure_sha256()
    deadline = started + budget["wall_seconds"]
    attempts, best, best_artifact, best_raw, best_value = [], None, None, None, None
    stop = "PLAN_COMPLETE"
    reference_binding = None
    index = 0
    while index < len(planned):
        if index >= budget["max_attempts"]:
            stop = "ATTEMPT_LIMIT"
            break
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            stop = "WALL_TIME_LIMIT"
            break
        spec = planned[index]
        # A retry has a directly measured predecessor. Do not promise that
        # this heuristic predicts runtime; avoid spending a known-small tail.
        if spec.get("minimum_remaining_seconds", 0) > remaining:
            stop = "INSUFFICIENT_RETRY_BUDGET"
            break
        attempt_id = "%03d" % (index + 1)
        options = dict(spec["controls"])
        algebra = options.pop("translation_algebra", selection.get("operator_algebra", operator_algebra))
        shape = options.pop("translation_shape", None if automatic else translation_shape)
        request = dict(config_path=config_path, hamiltonian_path=hamiltonian_path,
            scope_path=scope_path, reference_path=reference_path, attempt_id=attempt_id,
            levels=[spec["level"]], operator_algebra=algebra, translation_shape=shape,
            target_total_error=target_total_error, method_budget=method_budget,
            solver_options={**options, "solver_threads": budget["threads"]})
        limit = min(deadline, time.monotonic() + budget["attempt_seconds"])
        _progress("attempt %s level=%s start remaining_seconds=%.3f" % (attempt_id, spec["level"], remaining))
        outcome = _run_attempt(root, request, limit, budget, output_path / "attempts" / (attempt_id + ".log"))
        record = {"attempt_id": attempt_id, **spec, **outcome}
        attempts.append(record)
        index += 1
        _progress("attempt %s return reason=%s elapsed=%.3f" % (attempt_id, outcome["stop_reason"], outcome["wall_seconds"]))
        if outcome["stop_reason"] != "RETURNED":
            stop = outcome["stop_reason"]
            break
        if outcome["returncode"] != 0:
            stop = "WORKER_FAILED"
            break
        result_path = BR.sos_output_directory(run, attempt_id) + "/result.json"
        try:
            current, artifact, raw = _reopen_returned_stage(root, result_path, inputs, source_hash)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            record["reopen_failure"] = type(exc).__name__
            stop = "REOPEN_FAILED"
            break
        if artifact is not None and reference_path is not None:
            if reference_binding is not None and artifact["parent_artifacts"] != reference_binding:
                stop = "REFERENCE_CHANGED"
                break
            reference_binding = artifact["parent_artifacts"]
        record["result_path"] = result_path
        record["validation_seconds"] = current["timing"]["validation_seconds"]
        record["diagnostic"] = _diagnose(current, target, reference_path is not None)
        previous = best_value
        if artifact is not None:
            value = PH.parse_scalar(artifact["data"]["certified_lower_bound"]["exact"], PH.hamiltonian_field(h))
            if best_value is None or value > best_value:
                best, best_artifact, best_raw, best_value = current, artifact, raw, value
                record["improved_incumbent"] = True
            else:
                record["improved_incumbent"] = False
        if artifact is None:
            stop = "ATTEMPT_UNRESOLVED"
            break
        if current["comparison"]["status"] == "WITHIN_TARGET":
            stop = "TARGET_REACHED"
            break
        if reference_path is not None and current["comparison"]["status"] in ("UNRESOLVED", "INCONSISTENT_ESTIMATE"):
            stop = "REFERENCE_UNRESOLVED"
            break
        if spec["purpose"] == "numerical_refinement":
            if best_value is None or previous is not None and best_value - previous <= PH.hamiltonian_field(h).embed(target_exact / 10):
                stop = "NO_MEANINGFUL_IMPROVEMENT"
            continue
        action = record["diagnostic"]["action"]
        if automatic and spec["purpose"] == "structural_method" and action in (
                "IMPROVE_NUMERICAL_CONVERGENCE", "REDUCE_CERTIFICATE_REPAIR_LOSS"):
            refined = dict(spec["controls"])
            refined["solver_tolerance"] = refined.get("solver_tolerance", 1e-8) / 10
            refined["solver_max_iterations"] = 2 * refined.get("solver_max_iterations", 50000)
            refined["denominator_limit"] = 10 * refined.get("denominator_limit", 10**9)
            planned.append({"level": spec["level"], "purpose": "numerical_refinement",
                            "controls": refined, "minimum_remaining_seconds": outcome["wall_seconds"]})
    if best is None:
        result = {"schema_version": "sos-result-v1", "run": {"run_id": config["run"]["run_id"],
                      "method": "sos", "status": "UNRESOLVED", "run_config_path": config_path},
                  "inputs": inputs, "bounds": [], "artifacts": [], "validation": {},
                  "comparison": {"status": "UNRESOLVED", "target_total_error": str(target_exact),
                                 "reason": "no complete exact SOS attempt returned"}}
    else:
        result = copy.deepcopy(best)
        # The best artifact continues to reference its immutable attempt payloads.
        # Publish its exact already-validated bytes once at the common stage path.
        BR.write_run_metadata(root, output + "/energy_bound.json", best_artifact)
        artifact_path = output + "/energy_bound.json"
        if BR.run_file(root, artifact_path).read_bytes() != best_raw:
            raise RuntimeError("best artifact bytes changed during publication")
        result["artifacts"] = [{"artifact_type": BR.ARTIFACT_TYPE, "path": artifact_path,
                               "sha256": hashlib.sha256(BR.run_file(root, artifact_path).read_bytes()).hexdigest()}]
    if stop in ("TIME_LIMIT", "WALL_TIME_LIMIT", "MEMORY_LIMIT", "INSUFFICIENT_RETRY_BUDGET", "ATTEMPT_LIMIT"):
        result["run"]["status"] = "BUDGET_EXHAUSTED"
    elif stop == "ATTEMPT_UNRESOLVED":
        result["run"]["status"] = "UNRESOLVED"
    elif stop in ("WORKER_FAILED", "RESOURCE_MONITOR_FAILED", "REOPEN_FAILED", "REFERENCE_CHANGED"):
        result["run"]["status"] = "FAILED"
    result["selection"] = selection
    result["budget"] = {**budget, "parallel_workers": 1,
                        "memory_enforcement": plan["memory_policy"],
                        "peak_observed_worker_rss_bytes": max((a["peak_observed_worker_rss_bytes"] for a in attempts), default=0)}
    result["schedule"] = {"stop_reason": stop, "attempts": attempts,
                          "pending_attempts": planned[index:],
                          "best_attempt_result_path": next((a["result_path"] for a in attempts
                              if best is not None and a.get("result_path") == best["artifacts"][0]["path"].rsplit("/", 1)[0] + "/result.json"), None),
                          "controller_source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    total = time.monotonic() - started
    worker_time = sum(a["wall_seconds"] for a in attempts)
    validation = sum(a.get("validation_seconds", 0.0) for a in attempts)
    smoke = config["run"]["execution_stage"] == "smoke"
    result["timing"] = {"preparation_seconds": max(0.0, total - worker_time),
                        "smoke_seconds": max(0.0, worker_time - validation) if smoke else 0.0,
                        "production_seconds": 0.0 if smoke else max(0.0, worker_time - validation),
                        "validation_seconds": validation, "total_seconds": total}
    BR.write_run_metadata(root, output + "/result.json", result)
    return result
